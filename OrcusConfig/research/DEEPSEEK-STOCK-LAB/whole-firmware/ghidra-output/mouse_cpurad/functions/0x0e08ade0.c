
void FUN_0e08ade0(uint param_1)

{
  int *piVar1;
  int iVar2;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  
  piVar1 = DAT_0e08ae88;
  if ((*DAT_0e08ae88 != 0) && (*(ushort *)(*DAT_0e08ae88 + 3) == param_1)) {
    iVar2 = thunk_FUN_0e0802e6(DAT_0e08ae8c);
    if (iVar2 == 0) {
      thunk_FUN_0e080306(DAT_0e08ae8c,1);
      thunk_FUN_0e069b90(extraout_r1);
    }
    FUN_0e08aa98(*DAT_0e08ae90,*piVar1);
  }
  piVar1 = DAT_0e08ae94;
  if ((*DAT_0e08ae94 != 0) && (*(ushort *)(*DAT_0e08ae94 + 3) == param_1)) {
    iVar2 = thunk_FUN_0e0802e6(DAT_0e08ae8c);
    if (iVar2 == 0) {
      thunk_FUN_0e080306(DAT_0e08ae8c,1);
      thunk_FUN_0e069b90(extraout_r1_00);
    }
    FUN_0e08aa98(*DAT_0e08ae98,*piVar1);
  }
  if (*(ushort *)(*DAT_0e08ae9c + 3) == param_1) {
    FUN_0e08ac58();
  }
  if (*(ushort *)(*DAT_0e08aea0 + 3) == param_1) {
    FUN_0e08ac58();
  }
  if (*(ushort *)(*DAT_0e08aea4 + 3) == param_1) {
    FUN_0e08ac58();
  }
  if (*(ushort *)(*DAT_0e08aea8 + 3) == param_1) {
    FUN_0e08ac58();
    return;
  }
  return;
}

