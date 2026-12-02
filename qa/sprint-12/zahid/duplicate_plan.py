"""Derive the synchronized Spark scenario from the existing authenticated QA plan."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
READ_PLAN = ROOT / 'qa/sprint-11/jmeter/read.jmx'


def build(output):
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


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    build(parser.parse_args().output)
