plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.shakessalmon.nasinlukapona"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.shakessalmon.nasinlukapona"
        minSdk = 28
        targetSdk = 34
        versionCode = 2
        versionName = "0.10"
    }

    // The keyboard reads the same data and font as the web and iOS versions.
    sourceSets.getByName("main").assets.srcDirs("../../data", "../../fonts")

    // A fixed debug key (public, debug builds only), so a newer build installs over an older one.
    signingConfigs {
        getByName("debug") {
            storeFile = file("debug.keystore")
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }
    }

    testOptions.unitTests.isIncludeAndroidResources = true
    testOptions.unitTests.all { it.testLogging { events("passed", "failed"); exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL } }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.13")
}
