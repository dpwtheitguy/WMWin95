"""Immutable UI payload for one file drag; not an inode or content lock."""
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class FileDragSource:
    browser: object
    view: object
    directory: Path
    selection: frozenset
    sources: tuple

    @classmethod
    def capture(cls, browser):
        directory = Path(browser.directory)
        selection = frozenset(browser.selection)
        return cls(browser, browser.view, directory, selection,
                   tuple(directory / name for name in sorted(selection)))

    def matches(self, browser):
        return (browser is self.browser and browser.view is self.view
                and browser.directory == self.directory
                and frozenset(browser.selection) == self.selection)
