
void FUN_0e070040(uint param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 local_14;
  uint uStack_10;
  undefined4 uStack_c;
  
  if (*DAT_0e070098 == 1) {
    *DAT_0e07009c = 1;
    *DAT_0e0700a0 = 1;
  }
  else if (*DAT_0e0700a4 != param_1) {
    *DAT_0e0700a4 = (byte)param_1;
    uVar1 = DAT_0e0700a8;
    local_14 = 3;
    uStack_10 = param_1;
    uStack_c = param_4;
    while (iVar2 = FUN_0e07d418(uVar1,&local_14,0x3aa,0,param_1), iVar2 != 0) {
      FUN_0e06ff68();
    }
  }
  return;
}

