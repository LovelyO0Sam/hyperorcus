
void FUN_0e03efe4(ushort *param_1,undefined4 param_2)

{
  undefined1 uVar1;
  code *pcVar2;
  int local_c;
  
  pcVar2 = (code *)*DAT_0e03f02c;
  if ((pcVar2 != (code *)0x0) && (*(char *)(DAT_0e03f02c + 1) != '\0')) {
    if ((*param_1 & 0x4000) == 0) {
      if (*param_1 != 0x801) {
        return;
      }
      uVar1 = (undefined1)param_1[4];
      local_c = (uint)CONCAT21(CONCAT11((char)param_1[3],*(undefined1 *)((int)param_1 + 7)),uVar1)
                << 8;
    }
    else {
      uVar1 = 1;
      local_c = CONCAT31((int3)((uint)param_2 >> 8),1);
    }
    (*pcVar2)(&local_c,*(undefined4 *)(param_1 + 1),uVar1,pcVar2,param_1);
  }
  return;
}

