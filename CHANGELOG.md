# Changelog

## 2.0.0 (2026-12-13)


### Features


* merge closed segments with the generation rule ([b4d64f1](https://github.com/mark3ster/software_engineering_database/commit/b4d64f13fa1378db790b9cd93f00d2dfadf643f4))
* split the log into segments with a maximum size ([5c339b9](https://github.com/mark3ster/software_engineering_database/commit/5c339b9dbd9d279efbd82cb7c23195c017ad442d))


### Bug Fixes

* close files with context managers and fix ruff warnings ([8816fde](https://github.com/mark3ster/software_engineering_database/commit/8816fde78c91d7bac2f29c4a7b1bb027fbe4e381))
* discard a half-written line when the database starts ([3cdae96](https://github.com/mark3ster/software_engineering_database/commit/3cdae96b25cbe142f4ac8748b1dfa8eaeac4f745))
* open the datos folder in main.py ([0394876](https://github.com/mark3ster/software_engineering_database/commit/0394876492713409384043f7f96e93833dab0448))
* restore fsync lost in merge fd79795 ([c8d55f8](https://github.com/mark3ster/software_engineering_database/commit/c8d55f827817b9ff0f04bf22e4666a9ff2138c59))
* use newline=\n for 1-byte line breaks ([08ab1cb](https://github.com/mark3ster/software_engineering_database/commit/08ab1cbf06183e99deb81e0c7ff7f6356a8e53f6))
