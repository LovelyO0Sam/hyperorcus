
bool FUN_0e03ee40(undefined4 param_1)

{
  char cVar1;
  undefined4 *puVar2;
  
  puVar2 = DAT_0e03ee54;
  cVar1 = *(char *)(DAT_0e03ee54 + 1);
  if (cVar1 == '\0') {
    *(undefined1 *)(DAT_0e03ee54 + 1) = 1;
    *puVar2 = param_1;
  }
  return cVar1 != '\0';
}

