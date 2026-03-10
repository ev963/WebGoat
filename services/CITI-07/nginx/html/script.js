function resolveChallengePrefix() {
    const matched = window.location.pathname.match(/^\/challenge\d+/);
    return matched ? matched[0] : "/challenge7";
}

function toChallengePath(path) {
    return `${resolveChallengePrefix()}${path}`;
}

function wireRestoreLinks() {
    const sourceReset = document.getElementById("resetSourceRegistryLink");
    const aliasReset = document.getElementById("resetTenantAliasLink");

    if (sourceReset) {
        sourceReset.href = toChallengePath("/manager/source/update?endpoint=http://catalog_api:8081/catalog/policy");
    }

    if (aliasReset) {
        aliasReset.href = toChallengePath("/manager/tenant/update?alias=CitAPI-Production");
    }
}

function refreshSourceRegistry() {
    fetch(toChallengePath("/manager/source/view"))
        .then((response) => response.text())
        .then((data) => {
            document.getElementById("sourceRegistryResult").textContent = data;
        })
        .catch(() => {
            document.getElementById("sourceRegistryResult").textContent = "Unable to load source registry.";
        });
}

function refreshTenantAlias() {
    fetch(toChallengePath("/manager/tenant/view"))
        .then((response) => response.text())
        .then((data) => {
            document.getElementById("tenantAliasResult").textContent = data;
        })
        .catch(() => {
            document.getElementById("tenantAliasResult").textContent = "Unable to load tenant alias.";
        });
}

document.addEventListener("DOMContentLoaded", () => {
    wireRestoreLinks();
    refreshSourceRegistry();
    refreshTenantAlias();
});
