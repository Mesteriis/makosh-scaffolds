// The app's logic in plain Kotlin: no Android here, so its tests run on the JVM without a device.
plugins {
    alias(libs.plugins.kotlin.jvm)
}

// Bytecode for Java 17, built by whichever JDK runs Gradle (17 or newer): no toolchain to find or download.
java {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
}

kotlin {
    compilerOptions {
        jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
    }
}

dependencies {
    testImplementation(libs.junit)
}
