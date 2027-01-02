
uint FUN_0e0ba1fc(int *param_1,uint param_2)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  uint uVar4;
  
  iVar1 = *param_1;
  uVar4 = *(uint *)(iVar1 + 0x510);
  if ((iVar1 == DAT_0e0ba254) || (iVar1 == DAT_0e0ba254 + 0x1000)) {
    uVar2 = 0x140;
  }
  else if ((iVar1 == DAT_0e0ba258) || (iVar1 == DAT_0e0ba258 + 0x1000)) {
    uVar2 = 0x20;
  }
  else if (iVar1 == DAT_0e0ba258 + 0x2000) {
    uVar2 = 0x20;
  }
  else {
    uVar2 = 0x10;
  }
  uVar3 = (uint)((ulonglong)param_2 * (ulonglong)uVar2 >> 0x20);
  return uVar3 >> (uVar4 - 0x20 & 0xff) |
         (uint)((ulonglong)param_2 * (ulonglong)uVar2) >> (uVar4 & 0xff) |
         uVar3 << (0x20 - uVar4 & 0xff);
}

