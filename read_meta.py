import yaml

with open('/home/lenovo/Desktop/niteCTF26/challenges/psx-crawler/metadata.yml') as f:
    meta = yaml.safe_load(f)

print('Full metadata:')
print(yaml.dump(meta, default_flow_style=False))
print()

# Check all fields
for key, value in meta.items():
    print(f'{key}: {value!r}')