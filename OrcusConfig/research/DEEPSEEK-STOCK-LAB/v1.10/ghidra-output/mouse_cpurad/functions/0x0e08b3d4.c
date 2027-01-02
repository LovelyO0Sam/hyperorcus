
void FUN_0e08b3d4(undefined4 param_1)

{
  undefined1 uVar1;
  undefined4 *puVar2;
  code *UNRECOVERED_JUMPTABLE;
  
  switch(param_1) {
  case 0:
    uVar1 = *DAT_0e08b40c;
    puVar2 = DAT_0e08b410;
    goto LAB_0e08b3e8;
  case 1:
    uVar1 = *DAT_0e08b414;
    puVar2 = DAT_0e08b418;
LAB_0e08b3e8:
    FUN_0e08af9c(uVar1,*puVar2);
    return;
  case 2:
    UNRECOVERED_JUMPTABLE = (code *)*DAT_0e08b41c;
    break;
  case 3:
    UNRECOVERED_JUMPTABLE = (code *)DAT_0e08b41c[1];
    break;
  case 4:
    UNRECOVERED_JUMPTABLE = (code *)DAT_0e08b41c[2];
    break;
  default:
    goto switchD_0e08b3d8_default;
  }
  if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e08b3fc. Too many branches */
                    /* WARNING: Treating indirect jump as call */
    (*UNRECOVERED_JUMPTABLE)();
    return;
  }
switchD_0e08b3d8_default:
  return;
}

