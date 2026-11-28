// Checks the layout of docs/adr/0001-repository-layout.md over the files Git tracks or would add, and that the Core
// layer imports no UI framework. Prints each problem with the rule it breaks and exits with 1; exits with 0 when
// everything fits. Ignored files (.gitignore) are not looked at. Swift and Git only: `make layout`, part of `make check`.
import Foundation

let rootFiles: Set<String> = [
    ".editorconfig", ".gitattributes", ".gitignore", ".swift-format", "AGENTS.md", "CHANGELOG.md", "CLAUDE.md",
    "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "LICENSE", "Makefile", "Package.resolved", "Package.swift", "README.md",
    "README.ru.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
    // CI of the forge the project lives on.
    ".gitlab-ci.yml", "azure-pipelines.yml",
]
let rootFolders: Set<String> = ["docs", "scripts", "specs", "src", "tests", ".github", ".gitea"]
// Frameworks that draw or handle windows: the Core layer stays free of them, so its logic is tested without a UI.
let uiFrameworks: Set<String> = ["SwiftUI", "AppKit", "UIKit", "Cocoa", "Combine"]
// The layers by their targets in Package.swift.
let coreTarget = "{{module}}Core"
let uiTarget = "{{module}}UI"

func run(_ arguments: [String], in directory: String? = nil) -> (status: Int32, output: Data) {
    let process = Process()
    process.executableURL = URL(fileURLWithPath: "/usr/bin/env")
    process.arguments = arguments
    if let directory { process.currentDirectoryURL = URL(fileURLWithPath: directory) }
    let pipe = Pipe()
    process.standardOutput = pipe
    process.standardError = FileHandle.nullDevice
    do { try process.run() } catch { return (127, Data()) }
    let output = pipe.fileHandleForReading.readDataToEndOfFile()
    process.waitUntilExit()
    return (process.terminationStatus, output)
}

/// The layout rule a path breaks, or nil when it fits.
func misplaced(_ path: String) -> String? {
    let parts = path.split(separator: "/", omittingEmptySubsequences: false).map(String.init)
    if parts.count == 1 {
        return rootFiles.contains(path) ? nil : "the root holds only the project's own files; code goes to src/"
    }
    guard rootFolders.contains(parts[0]) else { return "no folder \(parts[0])/ in the layout" }
    switch parts[0] {
    case "src":
        if parts.count == 2 { return "src/ holds the targets' folders, no file of its own" }
        return nil
    case "tests":
        if parts.count == 2 { return "tests/ holds the test targets' folders, no file of its own" }
        return parts[1].hasSuffix("Tests") ? nil : "tests/ holds test targets, each named <Target>Tests"
    default:
        return path.hasSuffix(".swift") && parts[0] != "scripts" ? "code lives in src/, tests/ or scripts/" : nil
    }
}

/// The modules a Swift file imports.
func imports(_ text: String) -> [String] {
    text.split(whereSeparator: \.isNewline).compactMap { line in
        // `import SwiftUI;` ends the statement with a semicolon.
        let words = line.split(whereSeparator: { $0 == " " || $0 == "\t" || $0 == ";" }).map(String.init)
        guard let index = words.firstIndex(of: "import"),
            words[..<index].allSatisfy({
                $0.hasPrefix("@") || ["public", "internal", "private", "fileprivate", "package"].contains($0)
            }),
            index + 1 < words.count
        else { return nil }
        // `import struct SwiftUI.Color` names a kind before the module.
        let kinds: Set<String> = ["struct", "class", "enum", "protocol", "typealias", "func", "var", "let"]
        let module = kinds.contains(words[index + 1]) && index + 2 < words.count ? words[index + 2] : words[index + 1]
        return String(module.split(separator: ".").first ?? "")
    }
}

let top = run(["git", "rev-parse", "--show-toplevel"])
guard top.status == 0,
    let root = String(data: top.output, encoding: .utf8)?.trimmingCharacters(in: .whitespacesAndNewlines)
else {
    FileHandle.standardError.write(Data("check-repo-structure: run it inside the project's Git repository\n".utf8))
    exit(2)
}
let listed = run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], in: root)
let paths = listed.output.split(separator: 0).compactMap { String(data: Data($0), encoding: .utf8) }
    .filter { FileManager.default.fileExists(atPath: root + "/" + $0) }
var problems = paths.compactMap { path in misplaced(path).map { "\(path): \($0)" } }
for path in paths where path.hasPrefix("src/") && path.hasSuffix(".swift") {
    guard path.split(separator: "/")[1] == coreTarget else { continue }
    guard let text = try? String(contentsOfFile: root + "/" + path, encoding: .utf8) else {
        problems.append("\(path): not UTF-8 text, so its imports cannot be checked")
        continue
    }
    for module in imports(text) where uiFrameworks.contains(module) || module == uiTarget {
        problems.append("\(path): the Core layer imports no UI (\(module)); views go to the UI target")
    }
}
for problem in problems { FileHandle.standardError.write(Data((problem + "\n").utf8)) }
exit(problems.isEmpty ? 0 : 1)
