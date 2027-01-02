
undefined4 FUN_0e06e680(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  
  iVar2 = DAT_0e06e6d8;
  iVar1 = DAT_0e06e6d4;
  iVar5 = *(int *)(DAT_0e06e6d4 + 8);
  *(undefined4 *)(DAT_0e06e6d8 + 0x440) = 0;
  *(undefined4 *)(iVar2 + 0x20) = 1;
  iVar2 = (**(code **)(iVar5 + 0x20))(iVar1);
  iVar4 = 0xb;
  while (((iVar2 < 0 && (iVar2 != -0x78)) && (iVar4 = iVar4 + -1, iVar4 != 0))) {
    iVar2 = (**(code **)(iVar5 + 0x20))(iVar1,0);
  }
  *(uint *)(DAT_0e06e6dc + 0x490) = *(uint *)(DAT_0e06e6dc + 0x490) & 0xffffffdf;
  if (iVar2 < 0) {
    if (iVar2 == -0x78) {
      uVar3 = 1;
    }
    else {
      uVar3 = 0;
    }
  }
  else {
    uVar3 = 1;
  }
  return uVar3;
}

