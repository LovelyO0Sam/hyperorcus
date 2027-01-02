
void FUN_0e06c494(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  
  uVar2 = DAT_0e06c4d4;
  uVar1 = DAT_0e06c4d0;
  *DAT_0e06c4cc = 1;
  do {
    FUN_0e07d7b8(uVar1,param_2,0xffffffff,0xffffffff,param_4);
    FUN_0e07d750(uVar1);
    FUN_0e07d7b8(uVar2,extraout_r1,0xffffffff,0xffffffff);
    do {
      param_2 = extraout_r1_00;
    } while (*DAT_0e06c4d8 != '\0');
  } while( true );
}

