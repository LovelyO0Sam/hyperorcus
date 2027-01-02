
void FUN_0e08af9c(int param_1,int param_2)

{
  int iVar1;
  undefined4 extraout_r1;
  uint uVar2;
  
  uVar2 = (uint)*(byte *)(param_2 + 6);
  if (*(char *)(param_2 + 6) < '\0') {
    uVar2 = uVar2 & 0x7f;
  }
  iVar1 = thunk_FUN_0e08031e(DAT_0e08afe8);
  if (iVar1 == 0) {
    thunk_FUN_0e08033e(DAT_0e08afe8,2);
    thunk_FUN_0e069b90(extraout_r1);
  }
  if (*(char *)(uVar2 * 0xc + DAT_0e08afec + 10) == '\0') {
    FUN_0e08a828(*(undefined1 *)(param_2 + 6),param_1 != 0);
    return;
  }
  return;
}

