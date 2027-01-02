
void FUN_0e070018(uint param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 local_14;
  uint uStack_10;
  undefined4 uStack_c;
  
  if (*DAT_0e070070 == 1) {
    *DAT_0e070074 = 1;
    *DAT_0e070078 = 1;
  }
  else if (*DAT_0e07007c != param_1) {
    *DAT_0e07007c = (byte)param_1;
    uVar1 = DAT_0e070080;
    local_14 = 3;
    uStack_10 = param_1;
    uStack_c = param_4;
    while (iVar2 = FUN_0e07d3e0(uVar1,&local_14,0x3aa,0,param_1), iVar2 != 0) {
      FUN_0e06ff40();
    }
  }
  return;
}

