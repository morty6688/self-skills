import argparse
import json
import re
from pathlib import Path

import yaml


FUTU_PROVIDER = "mihomo-futu"
FUTU_RULE = f"RULE-SET,{FUTU_PROVIDER},__PROXY_GROUP__"
TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "full-routing.yaml"
LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
DOMAIN = re.compile(rf"{LABEL}(?:\.{LABEL})+", re.IGNORECASE | re.ASCII)


class UniqueKeysLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise yaml.YAMLError("expected a string YAML mapping key")
            if key in mapping:
                raise yaml.YAMLError(f"duplicate YAML key {key!r}")
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


def load_yaml(path):
    return yaml.load(path.read_text(encoding="utf-8-sig"), Loader=UniqueKeysLoader)


def rule_field(value):
    if not value.strip() or any(char in value for char in ",\r\n\0"):
        raise argparse.ArgumentTypeError("expected a non-empty rule field without commas or line breaks")
    return value


def process_name(value):
    rule_field(value)
    if "/" in value or "\\" in value:
        raise argparse.ArgumentTypeError("expected an executable name or Android package name without a path")
    return value


def futu_domains(source_path):
    source = load_yaml(source_path)
    payload = source.get("payload") if isinstance(source, dict) else None
    if not isinstance(payload, list) or not payload:
        raise ValueError("the source must contain a non-empty YAML payload list")
    entries = []
    for entry in payload:
        if not isinstance(entry, str):
            raise ValueError("an upstream rule is not a string")
        rule_type, separator, domain = entry.partition(",")
        if rule_type != "DOMAIN-SUFFIX" or not separator or len(domain) > 253 or not DOMAIN.fullmatch(domain):
            raise ValueError("only DOMAIN-SUFFIX entries with valid hostnames are supported")
        entries.append(f"DOMAIN-SUFFIX,{domain.lower()}")
    return list(dict.fromkeys(entries))


def argument_parser():
    parser = argparse.ArgumentParser(description="Render rules for an existing Mihomo subscription.")
    subcommands = parser.add_subparsers(dest="mode", required=True)
    full = subcommands.add_parser("full", help="render the full routing override")
    provider = subcommands.add_parser("futu-provider", help="render the Futu provider and rule entries")
    inline = subcommands.add_parser("futu-inline", help="render Futu as explicit pre-rules")
    for command in (full, provider, inline):
        command.add_argument("--proxy-group", required=True, type=rule_field)
        command.add_argument("--process-name", type=process_name)
        command.add_argument("--output", required=True, type=Path)
    full.add_argument("--match-policy", required=True, type=rule_field)
    full.add_argument("--format", choices=("yaml", "flclash-js"), default="yaml")
    for command in (full, provider):
        command.add_argument("--download-via", type=rule_field)
    inline.add_argument("--source", required=True, type=Path, help="local upstream Moomoo.yaml")
    inline.add_argument("--format", choices=("text", "yaml"), default="text")
    return parser


def render_flclash_script(config, proxy_group):
    return f"""function main(config) {{
  const requiredGroup = {json.dumps(proxy_group)};
  if (!(config["proxy-groups"] || []).some(function(group) {{ return group.name === requiredGroup; }})) {{
    throw new Error("The configured proxy group is missing from this subscription.");
  }}
  const providers = {json.dumps(config["rule-providers"], indent=2)};
  config["rule-providers"] = Object.assign({{}}, config["rule-providers"] || {{}}, providers);
  config.rules = {json.dumps(config["rules"], indent=2)};
  return config;
}}
"""


def render(args):
    process_rule = f"PROCESS-NAME,{args.process_name},{args.proxy_group}" if args.process_name else None
    if args.mode == "futu-inline":
        rules = [f"{entry},{args.proxy_group}" for entry in futu_domains(args.source)]
        if process_rule:
            rules.insert(0, process_rule)
        if args.format == "text":
            return "\n".join(rules) + "\n"
        return yaml.safe_dump(rules, allow_unicode=True, sort_keys=False)

    config = load_yaml(TEMPLATE)
    if args.mode == "full":
        rules = config["rules"]
        substitutions = {"__PROXY_GROUP__": args.proxy_group, "__MATCH_POLICY__": args.match_policy}
        # Let the serializer quote rule strings that contain YAML punctuation.
        config["rules"] = [
            ",".join(substitutions.get(field, field) for field in rule.split(","))
            for rule in rules
        ]
        if process_rule:
            config["rules"].insert(rules.index(FUTU_RULE) + 1, process_rule)
    else:
        rules = [f"RULE-SET,{FUTU_PROVIDER},{args.proxy_group}"]
        if process_rule:
            rules.append(process_rule)
        config = {"rule-providers": {FUTU_PROVIDER: config["rule-providers"][FUTU_PROVIDER]}, "rules": rules}
    if args.download_via:
        for provider in config["rule-providers"].values():
            provider["proxy"] = args.download_via
    if args.mode == "full" and args.format == "flclash-js":
        return render_flclash_script(config, args.proxy_group)
    return yaml.safe_dump(config, allow_unicode=True, sort_keys=False)


def main():
    parser = argument_parser()
    args = parser.parse_args()
    try:
        rendered = render(args)
        args.output.write_text(rendered, encoding="utf-8")
    except (OSError, ValueError, yaml.YAMLError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
