
char FUN_0e06ea3c(int param_1)

{
  byte bVar1;
  char cVar2;
  int iVar3;
  
  iVar3 = DAT_0e06ea6c + param_1 * 0x280;
  if (*(char *)(DAT_0e06ea6c + param_1 * 0x280) == '\0') {
    if (*(char *)(iVar3 + 1) != '\0') {
      return '\0';
    }
    bVar1 = *(byte *)(iVar3 + 4);
    iVar3 = ((uint)*(byte *)(iVar3 + 2) + (uint)bVar1) - (uint)*(byte *)(iVar3 + 3);
    cVar2 = (char)iVar3 - bVar1 * (char)(iVar3 / (int)(uint)bVar1);
  }
  else {
    cVar2 = *(char *)(iVar3 + 4) + -1;
  }
  return cVar2;
}

