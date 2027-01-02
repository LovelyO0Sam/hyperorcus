
void FUN_0e03c030(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uStack_14;
  undefined4 uStack_10;
  
  uVar2 = DAT_0e03c078;
  uStack_14 = param_2;
  uStack_10 = param_3;
  if (*(int *)(DAT_0e03c074 + 0x400) == 1) {
    *(undefined4 *)(DAT_0e03c074 + 0x600) = DAT_0e03c078;
    FUN_0e03c014();
  }
  FUN_0e03daf4(&uStack_14);
  FUN_0e03db74();
  thunk_FUN_0e03bfa0();
  iVar1 = DAT_0e03c074;
  *(undefined4 *)(DAT_0e03c07c + 0xff0) = 0;
  FUN_0e03bff0();
  do {
    *(undefined4 *)(iVar1 + 0x600) = uVar2;
    FUN_0e040598(0xf424,0);
  } while( true );
}

