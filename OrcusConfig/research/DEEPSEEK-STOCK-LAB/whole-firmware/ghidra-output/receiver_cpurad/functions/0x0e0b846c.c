
int FUN_0e0b846c(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined8 uVar3;
  
  iVar2 = *(int *)(param_1 + 0x10);
  FUN_0e0c2322(iVar2 + 200,DAT_0e0b84e8,param_3,param_4,param_4);
  FUN_0e0c2282(iVar2 + 0xb0,DAT_0e0b84ec);
  FUN_0e0c2186(iVar2 + 0xf8,0,1);
  iVar1 = FUN_0e0bac38(DAT_0e0b84f0);
  if (iVar1 == 0) {
    uVar3 = FUN_0e0bac5c(3,iVar2);
    if ((((int)uVar3 == 0) &&
        (iVar1 = FUN_0e0bb748(iVar2 + 0xf8,(int)((ulonglong)uVar3 >> 0x20),DAT_0e0b84f4,0),
        iVar1 == 0)) && (*(char *)(iVar2 + 0xc0) == '\x01')) {
      FUN_0e0bac50();
      iVar1 = FUN_0e0b8500(iVar2,4,DAT_0e0b84f8);
      if (iVar1 < 0) {
        return iVar1;
      }
      iVar1 = FUN_0e0bac38(DAT_0e0b84fc);
      if (iVar1 == 0) {
        return 0;
      }
    }
  }
  return -5;
}

