// Native Lovelace dashboard strategy; no persistent dashboard writes.
class InfrastructureNocStrategy extends HTMLElement {
  static registryDependencies = ["entities", "devices", "areas"];
  static noEditor = true;
  static getCreateSuggestions() {
    return { title: "Infrastructure NOC", icon: "mdi:monitor-dashboard" };
  }
  static async generate(config, hass) {
    return await hass.callWS({type: "infrastructure_noc/dashboard"});
  }
}
if (!customElements.get("ll-strategy-dashboard-infrastructure-noc")) {
  customElements.define("ll-strategy-dashboard-infrastructure-noc", InfrastructureNocStrategy);
}
window.customStrategies ||= [];
if (!window.customStrategies.some(s => s.type === "infrastructure-noc")) {
  window.customStrategies.push({type: "infrastructure-noc", strategyType: "dashboard",
    name: "Infrastructure NOC", description: "Automatically discover and monitor your infrastructure.",
    documentationURL: "https://github.com/ChristophKomenda/infrastructure-noc"});
}
