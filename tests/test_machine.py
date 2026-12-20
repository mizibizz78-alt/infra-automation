from src.machine import Machine


def test_machine():
    m = Machine(name="Web", os="UBUNTU", cpu=2, ram="4gb")
    assert m.to_dict() == {"name": "web", "os": "Ubuntu", "cpu": "2vCPU", "ram": "4GB"}
    assert "web" in str(m)
