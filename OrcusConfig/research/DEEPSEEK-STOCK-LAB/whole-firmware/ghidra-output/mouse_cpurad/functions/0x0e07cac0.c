
void FUN_0e07cac0(ushort *param_1,undefined4 param_2,undefined4 param_3)

{
  code *pcVar1;
  ushort uVar2;
  undefined1 local_c;
  undefined3 uStack_b;
  undefined4 uStack_8;
  
  pcVar1 = (code *)*DAT_0e07cae8;
  if ((pcVar1 != (code *)0x0) && (*(char *)(DAT_0e07cae8 + 1) != '\0')) {
    uVar2 = *param_1 & 0x4000;
    if ((*param_1 & 0x4000) != 0) {
      uVar2 = 1;
    }
    _local_c = CONCAT31((int3)((uint)param_2 >> 8),(char)uVar2);
    uStack_8 = param_3;
    (*pcVar1)(&local_c,*(undefined4 *)(param_1 + 1),pcVar1,uVar2,param_1);
  }
  return;
}

