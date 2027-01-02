
int FUN_0e07b938(undefined4 param_1,undefined4 param_2,int param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  undefined4 uStack_1c;
  
  uVar2 = param_2;
  iVar3 = param_3;
  uStack_1c = param_4;
  iVar1 = FUN_0e07b5ac();
  if (iVar1 == 0) {
    iVar1 = FUN_0e07b574(param_1,(int)&uStack_1c + 3);
    if (iVar1 == DAT_0e07b98c) {
      FUN_0e07b774(param_1,param_2,param_3,param_3 != 0,param_4,uVar2,iVar3);
      iVar3 = DAT_0e07b990;
      *(undefined1 *)(DAT_0e07b990 + 100) = uStack_1c._3_1_;
      *(undefined1 *)(iVar3 + 0x60) = 2;
    }
  }
  else {
    iVar1 = DAT_0e07b994;
  }
  return iVar1;
}

