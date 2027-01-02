
undefined4 FUN_0e06f3a0(uint param_1,int param_2,byte *param_3,undefined4 param_4)

{
  byte bVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  
  iVar2 = DAT_0e06f3fc;
  if (param_2 == 0) {
    uVar3 = 0;
  }
  else if (param_3 == (byte *)0x0) {
    uVar3 = 0;
  }
  else {
    iVar4 = 0;
    iVar5 = DAT_0e06f3fc;
    do {
      if (*(ushort *)(iVar4 * 0x44 + iVar2 + -6) == param_1) {
        bVar1 = *param_3;
        if (0x38 < bVar1) {
          *param_3 = 0x38;
        }
        FUN_0e0885fc(param_2,iVar5,*param_3,bVar1,param_4);
      }
      iVar4 = iVar4 + 1;
      FUN_0e06e6e0();
      iVar5 = iVar5 + 0x44;
    } while (iVar4 != 0x14);
    uVar3 = 1;
  }
  return uVar3;
}

