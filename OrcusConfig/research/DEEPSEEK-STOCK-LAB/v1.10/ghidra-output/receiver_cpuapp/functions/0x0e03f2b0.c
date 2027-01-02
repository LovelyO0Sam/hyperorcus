
void FUN_0e03f2b0(void)

{
  undefined4 uVar1;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  undefined4 uVar2;
  undefined4 extraout_r1_01;
  
  FUN_0e042938();
  FUN_0e03f408(0xffffffff,0xffffffff);
  FUN_0e03ee40(DAT_0e03f2fc);
  *DAT_0e03f300 = *DAT_0e03f300 + 1;
  FUN_0e03ee58();
  FUN_0e03fbd4(DAT_0e03f304,extraout_r1,0xffffffff,0xffffffff);
  uVar1 = DAT_0e03f308;
  uVar2 = extraout_r1_00;
  do {
    FUN_0e03fbd4(uVar1,uVar2,0xffffffff,0xffffffff);
    FUN_0e04293c(1);
    uVar2 = extraout_r1_01;
  } while( true );
}

