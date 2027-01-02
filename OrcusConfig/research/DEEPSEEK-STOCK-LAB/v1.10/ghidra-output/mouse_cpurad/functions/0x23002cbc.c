
void FUN_23002cbc(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 extraout_r1;
  
  uVar1 = DAT_23002d18;
  do {
    iVar2 = thunk_FUN_0e07d724(uVar1,param_2,0xffffffff,0xffffffff,param_4);
    if (iVar2 != 0) {
      switch(*(undefined1 *)(iVar2 + 5)) {
      case 2:
        uVar3 = 2;
        break;
      case 3:
        uVar3 = 3;
        break;
      default:
        goto switchD_23002cdc_caseD_4;
      case 6:
        uVar3 = 6;
        break;
      case 7:
        uVar3 = 7;
        break;
      case 9:
        uVar3 = 9;
      }
      FUN_23002a18(uVar3,iVar2 + 6,*(undefined1 *)(iVar2 + 4));
switchD_23002cdc_caseD_4:
      thunk_FUN_0e085ef8(iVar2);
    }
    thunk_FUN_0e06e0fc();
    thunk_FUN_0e06e134();
    param_2 = extraout_r1;
  } while( true );
}

