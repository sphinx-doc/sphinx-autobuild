"""Check how the command line configures the file watcher."""

from unittest.mock import ANY, MagicMock, Mock

import pytest

from sphinx_autobuild.__main__ import _parse_args, main


@pytest.mark.parametrize(
    ("options", "expected"),
    [
        ([], {}),
        (["--watch-step", "250"], {"step": 250}),
        (["--watch-step=1"], {"step": 1}),
        (["--watch-step=1600"], {"step": 1600}),
    ],
)
def test_watch_step(tmp_path, monkeypatch, options, expected):
    async def serve(server):
        app = server.config.app
        async with app.router.lifespan_context(app):
            pass

    watcher = MagicMock()
    builder = Mock()
    monkeypatch.setattr("uvicorn.Server.serve", serve)
    monkeypatch.setattr("watchfiles.awatch", watcher)
    monkeypatch.setattr("sphinx_autobuild.__main__.Builder", builder)
    source = tmp_path / "docs"
    extra = tmp_path / "theme"
    source.mkdir()
    extra.mkdir()
    paths = [str(source), str(tmp_path / "build")]

    main([*paths, "--no-initial", "--watch", str(extra), *options])

    assert builder.call_args.args[0] == paths
    watcher.assert_called_once_with(
        source.resolve(), extra.resolve(), watch_filter=ANY, **expected
    )


@pytest.mark.parametrize("value", ["0", "-1", "1601", "1.5"])
def test_invalid_watch_step(tmp_path, capsys, value):
    with pytest.raises(SystemExit) as exc:
        _parse_args([str(tmp_path), str(tmp_path / "build"), "--watch-step", value])

    assert exc.value.code == 2
    assert "--watch-step" in capsys.readouterr().err
