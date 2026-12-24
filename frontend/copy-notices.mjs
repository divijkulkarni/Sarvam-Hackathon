import { copyFile } from "node:fs/promises";

for (const file of ["LICENSE", "THIRD_PARTY_NOTICES.md"]) {
  await copyFile(
    new URL("../" + file, import.meta.url),
    new URL("./dist/" + file, import.meta.url),
  );
}
