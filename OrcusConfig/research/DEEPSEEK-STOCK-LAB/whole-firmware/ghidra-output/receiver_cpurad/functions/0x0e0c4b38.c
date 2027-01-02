
void FUN_0e0c4b38(void)

{
  if (*(char *)(DAT_0e0c4b60 + 8) != '\0') {
    if (*(ushort *)(DAT_0e0c4b64 + 6) != 0) {
      if (*DAT_0e0c4b68 + 1 < (uint)(*(ushort *)(DAT_0e0c4b64 + 6) >> 1)) {
        *DAT_0e0c4b68 = *DAT_0e0c4b68 + 1;
        return;
      }
      *DAT_0e0c4b68 = 0;
      FUN_0e0c4b08();
      return;
    }
  }
  return;
}

