
void FUN_0e07ef9c(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  undefined4 uVar3;
  undefined4 uStack_14;
  
  uVar3 = DAT_0e07efc8;
  puVar2 = DAT_0e07efc4;
  uVar1 = DAT_0e07efc0;
  uStack_14 = param_2;
  do {
    do {
      FUN_0e07d4cc(uVar1,&uStack_14,0xffffffff,0xffffffff,param_1);
    } while ((code *)*puVar2 == (code *)0x0);
    (*(code *)*puVar2)(uVar3);
  } while( true );
}

