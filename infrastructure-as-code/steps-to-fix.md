# Deleting one resource from a count-based deployment

With `count`, Terraform addresses resources by index (`foo[0]`, `foo[1]`, etc.). Removing index 1 would shift everything above it down, causing Terraform to modify or recreate foo[2..4]. The fix is to migrate to `for_each` with stable string keys, then drop the one you no longer want.

---

## Steps

### 1. Update the config to use `for_each`

Replace the `count` argument with a `for_each` over a local set. Keep all 5 keys for now — we remove the unwanted one after the state migration.

```hcl
locals {
  file_keys = toset(["0", "1", "2", "3", "4"])
}

resource "local_file" "foo" {
  for_each = local.file_keys
  content  = "# Some content for file ${each.key}"
  filename = "file${each.key}.txt"
}
```

### 2. Remap the state from count indices to for_each keys

Terraform's count-indexed addresses (`foo[0]`) and for_each-keyed addresses (`foo["0"]`) are different entries in state. Move each one across:

```bash
terraform state mv 'local_file.foo[0]' 'local_file.foo["0"]'
terraform state mv 'local_file.foo[1]' 'local_file.foo["1"]'
terraform state mv 'local_file.foo[2]' 'local_file.foo["2"]'
terraform state mv 'local_file.foo[3]' 'local_file.foo["3"]'
terraform state mv 'local_file.foo[4]' 'local_file.foo["4"]'
```

### 3. Verify the migration is clean

```bash
terraform plan
```

Should report: `No changes. Your infrastructure matches the configuration.`

### 4. Remove the unwanted resource from the map

Drop `"1"` from `local.file_keys`:

```hcl
locals {
  file_keys = toset(["0", "2", "3", "4"])
}
```

### 5. Apply

```bash
terraform apply
```

Terraform will plan exactly one destroy (`local_file.foo["1"]`). The other four resources are not touched because their keys haven't changed.

Run `terraform apply` one more time to confirm:

```
No changes. Your infrastructure matches the configuration.
```
