
int FUN_0e082aee(int param_1)

{
  int iVar1;
  byte bVar2;
  int iVar3;
  
  iVar3 = *(int *)(param_1 + 8);
  iVar1 = FUN_0e0828ba();
  if (iVar1 == 0) {
    iVar3 = -0x13;
  }
  else if ((int)((uint)*(byte *)(iVar1 + 0x14) << 0x1f) < 0) {
    iVar3 = (**(code **)(iVar3 + 0x1c))(param_1,iVar1);
    if (iVar3 == 0) {
      bVar2 = 0;
    }
    else {
      bVar2 = *(byte *)(iVar1 + 0x14) & 1;
    }
    *(byte *)(iVar1 + 0x14) = *(byte *)(iVar1 + 0x14) & 0xfe | bVar2;
  }
  else {
    iVar3 = -0x78;
  }
  return iVar3;
}

