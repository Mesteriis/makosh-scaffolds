.PHONY: build test lint check layout

# The Gradle wrapper downloads the Gradle of gradle/wrapper/gradle-wrapper.properties and checks its SHA-256.
build:
	./gradlew assembleDebug

test:
	./gradlew :domain:test :app:testDebugUnitTest

lint:
	./gradlew :app:lint

# Lint, the unit tests of both modules and a debug build; no emulator or device.
check: layout
	./gradlew check assembleDebug

layout:
	sh scripts/check-repo-structure.sh
