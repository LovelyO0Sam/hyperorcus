
void FUN_0e03eeb0(ushort *param_1,undefined4 param_2,undefined4 param_3)

{
  undefined1 uVar1;
  code *pcVar2;
  undefined1 local_c;
  undefined3 uStack_b;
  undefined4 uStack_8;
  
  pcVar2 = (code *)*DAT_0e03eee4;
  if ((pcVar2 != (code *)0x0) && (*(char *)(DAT_0e03eee4 + 1) != '\0')) {
    if ((int)((uint)*param_1 << 0x11) < 0) {
      uVar1 = 0;
    }
    else {
      if (*param_1 != 0x901) {
        return;
      }
      uVar1 = 1;
    }
    _local_c = CONCAT31((int3)((uint)param_2 >> 8),uVar1);
    uStack_8 = param_3;
    (*pcVar2)(&local_c,*(undefined4 *)(param_1 + 1),uVar1,pcVar2,param_1);
  }
  return;
}

