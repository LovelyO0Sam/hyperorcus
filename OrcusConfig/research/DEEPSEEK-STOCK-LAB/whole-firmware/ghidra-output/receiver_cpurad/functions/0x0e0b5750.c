
void FUN_0e0b5750(short param_1,char param_2,int param_3)

{
  uint uVar1;
  uint uVar2;
  int iVar3;
  bool bVar4;
  
  uVar1 = (uint)param_1;
  if (-1 < param_3 << 0x1f) {
    param_2 = param_2 + '\v';
  }
  bVar4 = -1 < (int)uVar1;
  if (bVar4) {
    uVar1 = uVar1 + 0xe0000000;
    iVar3 = param_3 << 0x1f;
  }
  else {
    iVar3 = DAT_0e0b577c;
  }
  if (bVar4) {
    uVar2 = uVar1 + 0xe100;
    *(char *)(uVar1 + 0xe400) = param_2 << 5;
  }
  else {
    uVar2 = uVar1 & 0xf;
  }
  if (!bVar4) {
    *(char *)(iVar3 + uVar2) = param_2 << 5;
  }
  return;
}

