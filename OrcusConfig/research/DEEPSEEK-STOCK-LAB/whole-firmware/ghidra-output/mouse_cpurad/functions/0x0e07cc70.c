
bool FUN_0e07cc70(undefined4 param_1)

{
  char cVar1;
  undefined4 *puVar2;
  
  puVar2 = DAT_0e07cc84;
  cVar1 = *(char *)(DAT_0e07cc84 + 1);
  if (cVar1 == '\0') {
    *(undefined1 *)(DAT_0e07cc84 + 1) = 1;
    *puVar2 = param_1;
  }
  return cVar1 != '\0';
}

