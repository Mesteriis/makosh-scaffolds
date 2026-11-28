.PHONY: build test lint fmt check layout run

build:
	swift build

test:
	swift test

# swift format comes with the Swift toolchain (Swift 6); .swift-format holds its settings.
lint:
	swift format lint --strict --recursive Package.swift src tests scripts

fmt:
	swift format --in-place --recursive Package.swift src tests scripts

check: layout lint build test

layout:
	swift scripts/check-repo-structure.swift

# Opens the app's window from the command line.
run:
	swift run {{module}}
