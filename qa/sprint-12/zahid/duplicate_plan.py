"""Derive the synchronized Spark scenario from the existing authenticated QA plan."""
import argparse
from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
READ_PLAN = ROOT / 'qa/sprint-11/jmeter/read.jmx'


def read_plan():
    plan = ET.parse(READ_PLAN)
    for parent in plan.iter('hashTree'):
        children = list(parent)
        for index, node in enumerate(children):
            if node.tag == 'ThreadGroup':
                group = node
                group_tree = children[index + 1]
                break
        else:
            continue
        break
    else:
        raise ValueError('No se encontró el grupo de usuarios del plan base.')

    return plan, group, group_tree


def build(output):
    plan, group, group_tree = read_plan()
    for prop, value in {'num_threads': '2', 'ramp_time': '1', 'duration': '35'}.items():
        group.find(f"stringProp[@name='ThreadGroup.{prop}']").text = value
    group.find(".//stringProp[@name='LoopController.loops']").text = '1'

    samples = list(group_tree)
    index = next(i for i, node in enumerate(samples) if node.get('testname') == 'patients')
    sampler, sampler_tree = samples[index:index + 2]
    sampler.set('testname', 'spark_duplicate')
    sampler.find("stringProp[@name='HTTPSampler.path']").text = '/api/v1/spark/run/unsupervised'
    sampler.find("stringProp[@name='HTTPSampler.method']").text = 'POST'

    assertion = sampler_tree.find("JSR223Assertion/stringProp[@name='script']")
    assertion.text = """import groovy.json.JsonSlurper
try {
    assert ['200', '202'].contains(prev.getResponseCode())
    def data = new JsonSlurper().parseText(prev.getResponseDataAsString())
    assert data.status.job_id instanceof String
    assert data.status.running
} catch (Throwable ignored) {
    AssertionResult.setFailure(true)
    AssertionResult.setFailureMessage('Respuesta de ejecución Spark fuera de contrato')
}
"""
    timer = ET.SubElement(sampler_tree, 'SyncTimer', guiclass='TestBeanGUI',
                          testclass='SyncTimer', testname='Dos solicitudes simultáneas', enabled='true')
    ET.SubElement(timer, 'intProp', name='groupSize').text = '2'
    ET.SubElement(timer, 'longProp', name='timeoutInMs').text = '5000'
    ET.SubElement(sampler_tree, 'hashTree')
    ET.indent(plan)
    plan.write(output, encoding='utf-8', xml_declaration=True)


def build_frequent_reads(output):
    """Keep the nominal baseline intact while exercising other critical reads."""
    plan, group, group_tree = read_plan()
    for prop, value in {'num_threads': '5', 'ramp_time': '5', 'duration': '35'}.items():
        group.find(f"stringProp[@name='ThreadGroup.{prop}']").text = value

    samples = list(group_tree)
    index = next(i for i, node in enumerate(samples) if node.get('testname') == 'patients')
    for name, path in (
        ('analytics', '/api/v1/analytics/dashboard'),
        ('spark_overview', '/api/v1/spark/overview'),
        ('studies_counts', '/api/v1/studies/counts'),
    ):
        sampler, sampler_tree = deepcopy(samples[index]), deepcopy(samples[index + 1])
        sampler.set('testname', name)
        sampler.find("stringProp[@name='HTTPSampler.path']").text = path
        assertion = sampler_tree.find("JSR223Assertion/stringProp[@name='script']")
        assertion.text = assertion.text.replace('  assert data.groups instanceof List\n', '')
        group_tree.extend((sampler, sampler_tree))
    ET.indent(plan)
    plan.write(output, encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--frequent-reads', action='store_true')
    args = parser.parse_args()
    (build_frequent_reads if args.frequent_reads else build)(args.output)
