
void FUN_0e06c89c(char *param_1)

{
  char cVar1;
  byte bVar2;
  undefined1 *puVar3;
  int iVar4;
  int iVar5;
  
  iVar4 = DAT_0e06c910;
  puVar3 = DAT_0e06c90c;
  cVar1 = *param_1;
  if (cVar1 == '\x04') {
    bVar2 = *(byte *)(DAT_0e06c910 + 5);
    *DAT_0e06c90c =
         (char)((uint)((int)(short)(ushort)*(byte *)(DAT_0e06c910 + 6) * (int)(short)(ushort)bVar2 +
                      0xff) >> 8);
    puVar3[1] = (char)((uint)((int)(short)(ushort)*(byte *)(iVar4 + 7) * (int)(short)(ushort)bVar2 +
                             0xff) >> 8);
    iVar5 = (int)(short)(ushort)*(byte *)(iVar4 + 8) * (int)(short)(ushort)bVar2;
  }
  else {
    if (cVar1 != '\x05') {
      if (cVar1 == '\0') {
        *DAT_0e06c90c = 0;
        puVar3[1] = 0;
        puVar3[2] = 0;
        return;
      }
      return;
    }
    iVar5 = (int)((uint)*(byte *)(DAT_0e06c910 + 5) * ((*DAT_0e06c914 & 0xffffff) >> 8) + 0xff) >> 8
    ;
    *DAT_0e06c90c = (char)(iVar5 * (uint)*(byte *)(DAT_0e06c910 + 6) + 0xff >> 8);
    puVar3[1] = (char)(iVar5 * (uint)*(byte *)(iVar4 + 7) + 0xff >> 8);
    iVar5 = (uint)*(byte *)(iVar4 + 8) * iVar5;
  }
  puVar3[2] = (char)((uint)(iVar5 + 0xff) >> 8);
  return;
}

