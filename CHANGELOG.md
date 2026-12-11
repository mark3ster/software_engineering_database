# Changelog

## 2.0.0 (2026-12-11)


### Features

* add index, rebuild_index, list and delete with tombstone ([a762d00](https://github.com/mark3ster/software_engineering_database/commit/a762d00ab3276191f86ab7721825e4e4ebd0962d)), closes [#24](https://github.com/mark3ster/software_engineering_database/issues/24)
* add index, rebuild_index, list, and tombstone-based delete ([970e90c](https://github.com/mark3ster/software_engineering_database/commit/970e90c87b6cf7c9e968debbae3bf8fa51932614))
* **main:** demonstrate set and delete operations ([4f5ef1c](https://github.com/mark3ster/software_engineering_database/commit/4f5ef1c5c2be8922a3daec9c7421783991a165b1))
* **main:** read preferences from datos.db ([7099794](https://github.com/mark3ster/software_engineering_database/commit/70997944009e1374962d016f75e0c0a49a971a35))
* merge closed segments with the generation rule ([6e34b08](https://github.com/mark3ster/software_engineering_database/commit/6e34b08e51f49cc920bb580aba6a7549f288b08f))
* merge closed segments with the generation rule ([b4d64f1](https://github.com/mark3ster/software_engineering_database/commit/b4d64f13fa1378db790b9cd93f00d2dfadf643f4))
* split the log into segments (phase 2) ([7004e0e](https://github.com/mark3ster/software_engineering_database/commit/7004e0ead8c3003401761d1a23b1994536577795))
* split the log into segments with a maximum size ([5c339b9](https://github.com/mark3ster/software_engineering_database/commit/5c339b9dbd9d279efbd82cb7c23195c017ad442d))


### Bug Fixes

* close files with context managers and fix ruff warnings ([8816fde](https://github.com/mark3ster/software_engineering_database/commit/8816fde78c91d7bac2f29c4a7b1bb027fbe4e381))
* **database:** correct delete ([1a3bad3](https://github.com/mark3ster/software_engineering_database/commit/1a3bad3d2b7ddabef9ee1a5427bcc8ca89857496))
* **database:** force writes to disk in set and delete ([987afc4](https://github.com/mark3ster/software_engineering_database/commit/987afc40d8d79a41af6cf26976eece1cf59488d6))
* **database:** keep leading spaces in keys on get (closes [#25](https://github.com/mark3ster/software_engineering_database/issues/25)) ([cbfc80e](https://github.com/mark3ster/software_engineering_database/commit/cbfc80ea608670b81f2aa2662397e54a594d41c1))
* **database:** keep leading spaces in keys on get (closes [#25](https://github.com/mark3ster/software_engineering_database/issues/25)) ([d0091d2](https://github.com/mark3ster/software_engineering_database/commit/d0091d26e189e31e15db38448a65670d8cad211d))
* discard a half-written line when the database starts ([3cdae96](https://github.com/mark3ster/software_engineering_database/commit/3cdae96b25cbe142f4ac8748b1dfa8eaeac4f745))
* discard half-written line after a power cut ([40cef8a](https://github.com/mark3ster/software_engineering_database/commit/40cef8adbc8cde2fbd4d7cb1db992504a1c9bee4))
* open the datos folder in main.py ([0394876](https://github.com/mark3ster/software_engineering_database/commit/0394876492713409384043f7f96e93833dab0448))
* restore fsync in append_line ([2baf914](https://github.com/mark3ster/software_engineering_database/commit/2baf914c3781cebe43f862631e1abc15bc226437))
* restore fsync lost in merge fd79795 ([c8d55f8](https://github.com/mark3ster/software_engineering_database/commit/c8d55f827817b9ff0f04bf22e4666a9ff2138c59))
* use newline=\n for 1-byte line breaks ([4c27047](https://github.com/mark3ster/software_engineering_database/commit/4c27047dcd2ab076b0f14c7c801de5ad6e08ed59))
* use newline=\n for 1-byte line breaks ([08ab1cb](https://github.com/mark3ster/software_engineering_database/commit/08ab1cbf06183e99deb81e0c7ff7f6356a8e53f6))


### Miscellaneous Chores

* release 2.0.0 ([3c78ca9](https://github.com/mark3ster/software_engineering_database/commit/3c78ca9881d0cf8fc6006e315afbe5f250207e12))
