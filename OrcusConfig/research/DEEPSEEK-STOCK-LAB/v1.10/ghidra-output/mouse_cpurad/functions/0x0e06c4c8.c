
void FUN_0e06c4c8(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  
  uVar2 = DAT_0e06c508;
  uVar1 = DAT_0e06c504;
  *DAT_0e06c500 = 1;
  do {
    FUN_0e07d7f0(uVar1,param_2,0xffffffff,0xffffffff,param_4);
    FUN_0e07d788(uVar1);
    FUN_0e07d7f0(uVar2,extraout_r1,0xffffffff,0xffffffff);
    do {
      param_2 = extraout_r1_00;
    } while (*DAT_0e06c50c != '\0');
  } while( true );
}

