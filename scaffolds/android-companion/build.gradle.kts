// Top-level Gradle build template. Pin AGP / Kotlin / Compose BOM in gradle/libs.versions.toml.
plugins {
    id("com.android.application") version "8.7.0" apply false
    id("com.android.library") version "8.7.0" apply false
    id("org.jetbrains.kotlin.android") version "2.0.21" apply false
}
