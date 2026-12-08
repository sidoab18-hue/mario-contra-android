plugins {
    id("com.android.application")
    kotlin("android")
}

android {
    namespace = "org.mariocontra.nes"
    compileSdk = 34

    defaultConfig {
        applicationId = "org.mariocontra.nes"
        minSdk = 21
        targetSdk = 34
        versionCode = (System.getenv("MC_VERSION_CODE") ?: "1").toInt()
        versionName = System.getenv("MC_VERSION") ?: "0.1.0"
    }

    // Release artefacts are unsigned here on purpose: signing keys must never
    // live in the repository. The workflow publishes *-unsigned artefacts and
    // the release step can attach a keystore from repository secrets.
    signingConfigs {
        create("ci") {
            val store = System.getenv("ANDROID_KEYSTORE_PATH")
            if (store != null) {
                storeFile = file(store)
                storePassword = System.getenv("ANDROID_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("ANDROID_KEY_ALIAS")
                keyPassword = System.getenv("ANDROID_KEY_PASSWORD")
            }
        }
    }

    buildTypes {
        getByName("debug") {
            isMinifyEnabled = false
        }
        getByName("release") {
            isMinifyEnabled = false
            if (System.getenv("ANDROID_KEYSTORE_PATH") != null) {
                signingConfig = signingConfigs.getByName("ci")
            }
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }

    // keep the ROM uncompressed so the player can stream it straight into
    // the embedded emulator without unpacking to disk first
    androidResources {
        noCompress += listOf("nes")
    }
}

dependencies {
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.webkit:webkit:1.11.0")
}
