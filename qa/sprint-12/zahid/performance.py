"""Run the S11 nominal workload or the S12 endurance test with JMeter CLI."""
import argparse
import json
from pathlib import Path
import os
import subprocess
from time import monotonic
import sys

import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S11 = ROOT / 'qa/sprint-11'
sys.path.insert(0, str(S11))
from performance import metrics  # runner is loaded under __main__

SCENARIOS = {'nominal': (10, 60, 360), 'endurance': (5, 1, 1200)}


def run(args):
    users, ramp, duration = SCENARIOS[args.case]
    args.out.mkdir(parents=True, exist_ok=False)
    results = args.out / 'results.jtl'
    java = os.getenv('JAVA_EXE', 'java')
    process = psutil.Process(args.api_pid)
    command = [
        java, '-Xms128m', '-Xmx512m', '-jar', str(args.jmeter.resolve() / 'bin/ApacheJMeter.jar'),
        '-n', '-t', str(S11 / 'jmeter/read.jmx'), '-l', str(results.resolve()),
        '-j', str((args.out / 'jmeter.log').resolve()),
        f'-Jusers={users}', f'-Jramp={ramp}', f'-Jduration={duration}', '-Jpause=1000',
        '-Jjmeter.save.saveservice.output_format=csv',
        '-Jjmeter.save.saveservice.response_data=false',
        '-Jjmeter.save.saveservice.response_data.on_error=false',
        '-Jjmeter.save.saveservice.samplerData=false',
        '-Jjmeter.save.saveservice.requestHeaders=false',
        '-Jjmeter.save.saveservice.responseHeaders=false',
        '-e', '-o', str((args.out / 'html').resolve()),
    ]
    started = monotonic()
    samples = []
    with (args.out / 'cli.txt').open('w') as output:
        with subprocess.Popen(command, cwd=args.jmeter / 'bin', stdout=output,
                              stderr=subprocess.STDOUT) as runner:
            while runner.poll() is None:
                samples.append({'elapsed_s': round(monotonic() - started),
                                'api_rss_mib': round(process.memory_info().rss / 1048576, 2)})
                try:
                    runner.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    continue
            if runner.returncode:
                raise SystemExit(runner.returncode)
    (args.out / 'memory.json').write_text(json.dumps(samples, indent=2) + '\n')
    values = metrics(results)
    values.update(users=users, ramp_seconds=ramp, scheduled_seconds=duration,
                  requests_per_second=round(values['samples'] / values['application_seconds'], 2),
                  max_api_rss_mib=max(sample['api_rss_mib'] for sample in samples))
    values['proposed_thresholds_met'] = (
        values['error_rate'] <= .01 and values['p95_ms'] <= 2000
        and values['observed_threads'] >= users and values['application_seconds'] >= duration - 20
    )
    (args.out / 'metrics.json').write_text(json.dumps(values, indent=2) + '\n')
    print(json.dumps(values, indent=2))
    return 0 if values['proposed_thresholds_met'] else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', choices=SCENARIOS, required=True)
    parser.add_argument('--jmeter', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--api-pid', type=int, required=True)
    raise SystemExit(run(parser.parse_args()))
