
void FUN_230024c8(uint param_1)

{
  int *piVar1;
  int iVar2;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  
  piVar1 = DAT_23002570;
  if ((*DAT_23002570 != 0) && (*(ushort *)(*DAT_23002570 + 3) == param_1)) {
    iVar2 = thunk_FUN_0e08031e(DAT_23002574);
    if (iVar2 == 0) {
      thunk_FUN_0e08033e(DAT_23002574,1);
      thunk_FUN_0e069b90(extraout_r1);
    }
    FUN_23002180(*DAT_23002578,*piVar1);
  }
  piVar1 = DAT_2300257c;
  if ((*DAT_2300257c != 0) && (*(ushort *)(*DAT_2300257c + 3) == param_1)) {
    iVar2 = thunk_FUN_0e08031e(DAT_23002574);
    if (iVar2 == 0) {
      thunk_FUN_0e08033e(DAT_23002574,1);
      thunk_FUN_0e069b90(extraout_r1_00);
    }
    FUN_23002180(*DAT_23002580,*piVar1);
  }
  if (*(ushort *)(*DAT_23002584 + 3) == param_1) {
    FUN_23002340();
  }
  if (*(ushort *)(*DAT_23002588 + 3) == param_1) {
    FUN_23002340();
  }
  if (*(ushort *)(*DAT_2300258c + 3) == param_1) {
    FUN_23002340();
  }
  if (*(ushort *)(*DAT_23002590 + 3) == param_1) {
    FUN_23002340();
    return;
  }
  return;
}

