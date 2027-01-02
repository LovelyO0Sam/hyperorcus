
void FUN_0e06c918(char *param_1)

{
  char cVar1;
  undefined1 uVar2;
  undefined1 *puVar3;
  uint *puVar4;
  int iVar5;
  
  puVar3 = DAT_0e06c96c;
  cVar1 = *param_1;
  if (cVar1 == '\x04') {
    *DAT_0e06c96c = 4;
    iVar5 = (uint)*(byte *)(DAT_0e06c970 + 4) * 0xe9 + DAT_0e06c970;
    puVar3[5] = *(undefined1 *)(iVar5 + 0xd);
    puVar3[6] = *(undefined1 *)(iVar5 + 0x22);
    uVar2 = *(undefined1 *)(iVar5 + 0x24);
    puVar3[7] = *(undefined1 *)(iVar5 + 0x23);
    puVar3[8] = uVar2;
  }
  else {
    if (cVar1 == '\x05') {
      FUN_0e06c790(0);
      puVar4 = DAT_0e06c974;
    }
    else {
      if (cVar1 != '\x01') {
        return;
      }
      FUN_0e06c7e0();
      puVar4 = DAT_0e06c968;
    }
    *puVar4 = *puVar4 | 0x20;
  }
  return;
}

