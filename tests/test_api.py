import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from gnawbone.api.python import Gnawbone


class TestPythonAPI:
    def test_create_gnawbone(self):
        gb = Gnawbone()
        assert gb is not None

    def test_list_providers(self):
        gb = Gnawbone()
        providers = gb.list_providers()
        assert "ollama" in providers

    def test_list_nodes(self):
        gb = Gnawbone()
        nodes = gb.list_nodes()
        assert "builtin.echo" in nodes
        assert "builtin.logic.if_else" in nodes

    def test_create_agent(self):
        gb = Gnawbone()
        agent = gb.create_agent(name="test", provider="ollama")
        assert agent is not None
        assert agent.config.name == "test"
        assert agent.config.provider_name == "ollama"

    def test_run_flowchain(self):
        gb = Gnawbone()
        demo = Path(__file__).parent.parent / "demo_flowchains" / "demo_1_hello.json"
        assert demo.exists()

        result = gb.run_flowchain(demo)
        assert "Hello" in str(result)


class TestCLI:
    def test_cli_help(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "gnawbone", "--help"],
            capture_output=True, text=True, cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "run" in result.stdout
        assert "discover" in result.stdout
        assert "chat" in result.stdout
        assert "list" in result.stdout
        assert "webflow" in result.stdout
        assert "serve" in result.stdout

    def test_cli_list(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "gnawbone", "list"],
            capture_output=True, text=True, cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "builtin.echo" in result.stdout

    def test_cli_run(self):
        import subprocess
        demo = Path(__file__).parent.parent / "demo_flowchains" / "demo_1_hello.json"
        result = subprocess.run(
            [sys.executable, "-m", "gnawbone", "run", str(demo)],
            capture_output=True, text=True, cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "Hello" in result.stdout


class TestRestAPI:
    def test_create_app(self):
        from gnawbone.api.rest import create_app
        gb = Gnawbone()
        app = create_app(gb)
        assert app is not None
        assert app.title == "Gnawbone API"

    def test_health_endpoint(self):
        from gnawbone.api.rest import create_app
        gb = Gnawbone()
        app = create_app(gb)

        from fastapi.testclient import TestClient
        client = TestClient(app)
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_providers_endpoint(self):
        from gnawbone.api.rest import create_app
        gb = Gnawbone()
        app = create_app(gb)

        from fastapi.testclient import TestClient
        client = TestClient(app)
        response = client.get("/api/v1/providers")
        assert response.status_code == 200
        assert "ollama" in response.json()

    def test_nodes_endpoint(self):
        from gnawbone.api.rest import create_app
        gb = Gnawbone()
        app = create_app(gb)

        from fastapi.testclient import TestClient
        client = TestClient(app)
        response = client.get("/api/v1/nodes")
        assert response.status_code == 200
        assert "builtin.echo" in response.json()


class TestMCP:
    def test_create_mcp_server(self):
        from gnawbone.api.mcp import create_mcp_server
        gb = Gnawbone()
        server = create_mcp_server(gb)
        assert server is not None


if __name__ == "__main__":
    import inspect

    tests = [
        TestPythonAPI,
        TestCLI,
        TestRestAPI,
        TestMCP,
    ]

    passed = 0
    failed = 0

    for cls in tests:
        obj = cls()
        methods = [m for m in dir(obj) if m.startswith("test_")]
        for method_name in methods:
            full = f"{cls.__name__}.{method_name}"
            try:
                getattr(obj, method_name)()
                print(f"  ✅ {full}")
                passed += 1
            except Exception as e:
                print(f"  ❌ {full}: {e}")
                import traceback
                traceback.print_exc()
                failed += 1

    print(f"\n  Results: {passed} passed, {failed} failed")
    sys.exit(1 if failed > 0 else 0)
