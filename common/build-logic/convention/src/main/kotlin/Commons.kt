import com.android.build.api.dsl.CommonExtension
import org.gradle.api.JavaVersion
import org.gradle.api.Project
import org.gradle.api.artifacts.VersionCatalogsExtension
import org.gradle.kotlin.dsl.getByType
import org.jetbrains.kotlin.gradle.dsl.JvmTarget
import org.jetbrains.kotlin.gradle.tasks.KotlinCompile

internal val Project.libs
    get() = extensions.getByType<VersionCatalogsExtension>().named("libs")

fun CommonExtension.basicConfig(project: Project) {
    compileSdk = project.libs.findVersion("compileSdk").get().toString().toInt()
    defaultConfig.apply {
        minSdk = project.libs.findVersion("minSdk").get().toString().toInt()
    }
    buildTypes.apply {
        getByName("debug").apply {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
            if (
                (project.findProperty("support.isIncludeKspFolder")
                    ?.toString()
                    ?: "false").toBoolean()
            ) {
                sourceSets.getByName("debug").kotlin.srcDirs("./build/generated/ksp/debug/kotlin")
            }
        }
        getByName("release").apply {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
    compileOptions.apply {
        sourceCompatibility(JavaVersion.VERSION_17)
        targetCompatibility(JavaVersion.VERSION_17)
    }
    project.tasks.withType(KotlinCompile::class.java) {
        compilerOptions {
            jvmTarget.set(
                JvmTarget.JVM_17
            )
        }
    }
    composeOptions.apply {
        kotlinCompilerExtensionVersion = "1.5.15"
    }
}

/**
 * 将点分隔的整数版本号转换为版本代码。
 * 不足四段时在末尾补零，再依次按 acc * 100 + item 合并。
 * 例如：1.0 -> 1000000
 */
fun String.toVersionCode(): Int {
    val numberList = this
        .split(".")
        .map {
            it.toInt()
        }
        .toMutableList()
    (0 until (4 - numberList.size)).forEach { _ ->
        numberList.add(0)
    }
    return numberList.reduce { acc, item -> acc * 100 + item }
}