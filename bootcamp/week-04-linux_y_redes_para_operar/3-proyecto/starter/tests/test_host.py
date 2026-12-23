"""Contrato de host.py. No cambies este archivo: tu código tiene que cumplirlo."""

from host import cpu_percent, memory_percent, pressure, saturated

BEFORE = "cpu  100 0 100 700 100 0 0 0 50 0\ncpu0 1 1 1 1 1 1 1 1 1 1\n"
AFTER = "cpu  175 0 125 850 150 0 0 0 90 0\ncpu0 1 1 1 1 1 1 1 1 1 1\n"
MEMINFO = "MemTotal: 1000 kB\nMemFree: 100 kB\nMemAvailable: 400 kB\nHugePages_Total: 0\n"
CALM = {
    "cpu_percent": 10.0,
    "memory_percent": 40.0,
    "disk_percent": 50.0,
    "cpu_pressure": 0.0,
    "memory_pressure": 0.0,
    "io_pressure": 0.0,
}


def test_cpu_is_the_difference_between_two_readings():
    # 100 ticks ocupados de 300. iowait es espera, y guest ya va incluido en user.
    assert cpu_percent(BEFORE, AFTER) == 33.3


def test_cpu_without_elapsed_time_is_zero():
    assert cpu_percent(BEFORE, BEFORE) == 0


def test_memory_uses_available_and_not_free():
    assert memory_percent(MEMINFO) == 60.0


def test_pressure_reads_some_avg10():
    text = "some avg10=12.50 avg60=3.00 avg300=1.00 total=9\nfull avg10=99.00 avg60=0.00 avg300=0.00 total=1\n"
    assert pressure(text) == 12.5


def test_pressure_is_none_when_the_kernel_lacks_it():
    assert pressure("") is None


def test_calm_host_has_nothing_saturated():
    assert saturated(CALM) == []


def test_each_resource_is_reported_by_use_or_by_pressure():
    assert saturated(CALM | {"cpu_percent": 99.0}) == ["cpu"]
    assert saturated(CALM | {"memory_pressure": 80.0}) == ["memory"]
    assert saturated(CALM | {"disk_percent": 97.0, "cpu_pressure": 90.0}) == ["cpu", "disk"]


def test_missing_pressure_does_not_break_the_verdict():
    assert saturated(CALM | {"cpu_pressure": None}) == []
