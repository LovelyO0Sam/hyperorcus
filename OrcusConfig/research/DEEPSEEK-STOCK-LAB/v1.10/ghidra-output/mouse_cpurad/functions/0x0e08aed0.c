
void FUN_0e08aed0(uint param_1)

{
  int *piVar1;
  int iVar2;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  
  piVar1 = DAT_0e08af78;
  if ((*DAT_0e08af78 != 0) && (*(ushort *)(*DAT_0e08af78 + 3) == param_1)) {
    iVar2 = thunk_FUN_0e08031e(DAT_0e08af7c);
    if (iVar2 == 0) {
      thunk_FUN_0e08033e(DAT_0e08af7c,1);
      thunk_FUN_0e069b90(extraout_r1);
    }
    FUN_0e08ab88(*DAT_0e08af80,*piVar1);
  }
  piVar1 = DAT_0e08af84;
  if ((*DAT_0e08af84 != 0) && (*(ushort *)(*DAT_0e08af84 + 3) == param_1)) {
    iVar2 = thunk_FUN_0e08031e(DAT_0e08af7c);
    if (iVar2 == 0) {
      thunk_FUN_0e08033e(DAT_0e08af7c,1);
      thunk_FUN_0e069b90(extraout_r1_00);
    }
    FUN_0e08ab88(*DAT_0e08af88,*piVar1);
  }
  if (*(ushort *)(*DAT_0e08af8c + 3) == param_1) {
    FUN_0e08ad48();
  }
  if (*(ushort *)(*DAT_0e08af90 + 3) == param_1) {
    FUN_0e08ad48();
  }
  if (*(ushort *)(*DAT_0e08af94 + 3) == param_1) {
    FUN_0e08ad48();
  }
  if (*(ushort *)(*DAT_0e08af98 + 3) == param_1) {
    FUN_0e08ad48();
    return;
  }
  return;
}

