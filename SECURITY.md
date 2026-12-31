# Security policy

## Supported versions

Only the latest release of `aiohomematic-config` receives fixes. The integration
[Homematic(IP) Local for OpenCCU](https://github.com/SukramJ/homematicip_local)
pins a version and takes a fix over with a release of its own.

## Reporting a security problem

Report it privately through GitHub:
<https://github.com/SukramJ/aiohomematic-config/security/advisories/new>.
Do not open a public issue. Include the version
(`aiohomematic_config.const.VERSION`) and the steps or the data that reproduce
it. Remove addresses, names and codes of your own system first; an exported
configuration can contain them.

## Scope

In scope is what the data handed to this package can do to the program that uses
it: an imported configuration, and the descriptions, names and types a CCU
reports. The workflows and requirements that build and publish the package are
in scope too, and so is a release that does not match the tag it names.

Out of scope: who may call the functions of this package. It has no users and no
network access; the program that uses it decides about both.
