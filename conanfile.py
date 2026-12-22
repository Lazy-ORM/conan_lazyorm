from conan import ConanFile
from conan.tools.cmake import CMakeToolchain, CMake, cmake_layout, CMakeDeps
from conan.tools.files import copy, get
import os


class lazyormRecipe(ConanFile):
    name = "lazyorm"
    version = "1.1.0"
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

    # lazy-variant submodule pinned by the v1.1.0 tag
    lazy_variant_commit = "05a35f87d828b6e1c3b9a59b8789f5c0eb69eb70"

    def source(self):
        get(self,
            f"https://github.com/Lazy-ORM/lazy-orm-cpp/archive/refs/tags/v{self.version}.tar.gz",
            sha256="a217b372bd881296555f97236eb98b70881ebf0abe50699d4262c1c94c82e9a9",
            strip_root=True)
        get(self,
            f"https://github.com/mmjvox/lazy-variant/archive/{self.lazy_variant_commit}.tar.gz",
            sha256="fdd5f97261ad12a2f20881ff15aa7e0c485e3ab359f49f639fd33c3503caadb7",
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
