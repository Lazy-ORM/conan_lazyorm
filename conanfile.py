from conan import ConanFile
from conan.tools.cmake import CMakeToolchain, CMake, cmake_layout, CMakeDeps
from conan.tools.files import copy, get
import os


class lazyormRecipe(ConanFile):
    name = "lazyorm"
    version = "1.2.0"
    package_type = "library"

    # Optional metadata
    license = "MIT"
    author = "mmjvox"
    url = "https://github.com/Lazy-ORM/lazy-orm-cpp"
    description = "A C++20 SQL query builder for PostgreSQL, MariaDB, and SQLite"
    topics = ("orm", "sql", "postgresql", "mariadb", "sqlite", "cpp20")

    # Binary configuration
    settings = "os", "compiler", "build_type", "arch"
    options = {"shared": [True, False], "fPIC": [True, False]}
    default_options = {"shared": False, "fPIC": True}

    # lazy-variant submodule pinned by the v1.2.0 tag
    lazy_variant_commit = "4a9fca85aca9eb01adadf8e6ef0d33d189024854"

    def source(self):
        get(self,
            f"https://github.com/Lazy-ORM/lazy-orm-cpp/archive/refs/tags/v{self.version}.tar.gz",
            sha256="4518cdb4050f0fac34a8f115056da370deff6416acd06fef4e0c41baff3fd972",
            strip_root=True)
        get(self,
            f"https://github.com/mmjvox/lazy-variant/archive/{self.lazy_variant_commit}.tar.gz",
            sha256="7996af933d199d4a0cea863d0537adb805b7e6f950808720111d3de6d2d208e9",
            strip_root=True,
            destination="lazy-variant")

    def config_options(self):
        if self.settings.os == "Windows":
            self.options.rm_safe("fPIC")

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def layout(self):
        cmake_layout(self)

    def generate(self):
        deps = CMakeDeps(self)
        deps.generate()
        tc = CMakeToolchain(self)
        # always use the bundled lazy-variant submodule pinned by the release
        tc.variables["CMAKE_DISABLE_FIND_PACKAGE_lazyvariant"] = True
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        cmake = CMake(self)
        cmake.install()
        copy(self, "LICENSE", self.source_folder,
             os.path.join(self.package_folder, "licenses"))

    def package_info(self):
        self.cpp_info.libs = ["lazyorm", "lazyvariant"]
        self.cpp_info.includedirs = ["include", "include/LazyOrm", "include/LazyVariant"]
        self.cpp_info.set_property("cmake_file_name", "lazyorm")
        self.cpp_info.set_property("cmake_target_name", "lazyorm::lazyorm")
