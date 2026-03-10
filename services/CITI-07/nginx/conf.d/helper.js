var fs = require("fs");

var tenantAliasPath = "/tmp/citapi_tenant_alias";
var sourceRegistryPath = "/tmp/citapi_source_registry";

function readTenantAlias() {
    return fs.readFileSync(tenantAliasPath);
}

function readSourceRegistry() {
    return fs.readFileSync(sourceRegistryPath);
}

function update_tenant_alias(r) {
    let args = r.args;
    if (!args.alias) {
        r.return(400, "Missing alias parameter");
        return;
    }
    fs.writeFileSync(tenantAliasPath, args.alias);
    r.return(200, "Tenant alias updated: " + args.alias);
}

function get_tenant_alias(r) {
    r.return(200, readTenantAlias());
}

function update_source_registry(r) {
    let args = r.args;
    if (!args.endpoint) {
        r.return(400, "Missing endpoint parameter");
        return;
    }
    fs.writeFileSync(sourceRegistryPath, args.endpoint);
    r.return(200, "Policy source endpoint updated: " + args.endpoint);
}

function get_source_registry(r) {
    r.return(200, readSourceRegistry());
}

function legacy_set_api(r) {
    update_source_registry(r);
}

function legacy_get_api(r) {
    get_source_registry(r);
}

function legacy_set_name(r) {
    let args = r.args;
    if (!args.name) {
        r.return(400, "Missing name parameter");
        return;
    }
    fs.writeFileSync(tenantAliasPath, args.name);
    r.return(200, "Tenant alias updated: " + args.name);
}

function legacy_get_name(r) {
    get_tenant_alias(r);
}

export default {
    update_tenant_alias,
    get_tenant_alias,
    update_source_registry,
    get_source_registry,
    legacy_set_api,
    legacy_get_api,
    legacy_set_name,
    legacy_get_name,
};
