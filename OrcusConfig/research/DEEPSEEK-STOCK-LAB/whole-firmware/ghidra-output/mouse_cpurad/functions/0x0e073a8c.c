
void FUN_0e073a8c(char *param_1)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  code *UNRECOVERED_JUMPTABLE;
  
  iVar1 = *(int *)(DAT_0e073b20 + 0x488) << 0x14;
  if ((iVar1 < 0) && (*(int *)(DAT_0e073b20 + 0x22c) != 0)) {
    *(undefined4 *)(DAT_0e073b20 + 0x22c) = 0;
    iVar3 = *DAT_0e073b24;
    *DAT_0e073b24 = iVar3 + 1;
    if (*(int *)(param_1 + 8) != 0) {
      if (iVar3 + 1 == *(int *)(param_1 + 8)) {
        uVar2 = 0;
      }
      else {
        uVar2 = 0xc35;
      }
      FUN_0e07dbc4(DAT_0e073b28,iVar1,uVar2,0);
    }
  }
  if ((*(int *)(DAT_0e073b20 + 0x488) << 0x19 < 0) && (*(int *)(DAT_0e073b20 + 0x218) != 0)) {
    *(undefined4 *)(DAT_0e073b20 + 0x218) = 0;
    if (*param_1 == '\x01') {
      iVar1 = *DAT_0e073b2c;
      *DAT_0e073b2c = iVar1 + 1;
      if (iVar1 + 1 == *(int *)(param_1 + 8)) {
        FUN_0e073a3c();
        UNRECOVERED_JUMPTABLE = *(code **)(param_1 + 0xc);
LAB_0e073afc:
                    /* WARNING: Could not recover jumptable at 0x0e073b00. Too many branches */
                    /* WARNING: Treating indirect jump as call */
        (*UNRECOVERED_JUMPTABLE)();
        return;
      }
    }
    else if ((*param_1 == '\x06') &&
            (iVar1 = *DAT_0e073b2c, *DAT_0e073b2c = iVar1 + 1, iVar1 + 1 == *(int *)(param_1 + 0xc))
            ) {
      FUN_0e073a3c();
      UNRECOVERED_JUMPTABLE = *(code **)(param_1 + 0x10);
      goto LAB_0e073afc;
    }
  }
  return;
}

