from src.machine import Machine
from src.provisioner import MockProvisioner, ProvisioningError, Status


def test_simulation(monkeypatch):
    m = Machine(name="web", os="ubuntu", cpu=1, ram=1)
    run = MockProvisioner().provision
    a, b = run(m), run(m)
    assert a.status == Status.RUNNING and a.instance_id.startswith("sim-")
    assert a.instance_id != b.instance_id

    def fail():
        raise ProvisioningError("offline")

    monkeypatch.setattr("src.provisioner.uuid4", fail)
    assert run(m).status == Status.FAILED
