
void FUN_0e03bc8c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 *puVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 extraout_r1;
  undefined4 local_1c;
  undefined4 uStack_18;
  undefined4 uStack_14;
  
  local_1c = param_2;
  uStack_18 = param_3;
  uStack_14 = param_4;
  FUN_0e041850(DAT_0e03bce4);
  FUN_0e04186c(DAT_0e03bce4,&uStack_18,DAT_0e03bce8);
  FUN_0e03fbd4(DAT_0e03bcec,extraout_r1,0x61b,0,param_1);
  uVar3 = DAT_0e03bcf8;
  uVar2 = DAT_0e03bcf4;
  puVar1 = DAT_0e03bcf0;
  do {
    iVar4 = FUN_0e03f914(uVar2,DAT_0e03bcf0,1,0);
    if (iVar4 == 0) {
      local_1c = CONCAT13(puVar1[1],CONCAT12(*puVar1,(short)uVar3));
      FUN_0e041894(&uStack_18,&local_1c);
    }
    thunk_FUN_0e040598(0x20,0);
  } while( true );
}

