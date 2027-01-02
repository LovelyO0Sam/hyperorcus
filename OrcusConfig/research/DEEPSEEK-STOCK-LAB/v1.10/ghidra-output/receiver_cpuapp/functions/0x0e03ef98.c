
void FUN_0e03ef98(ushort *param_1,undefined4 param_2)

{
  ushort uVar1;
  undefined1 uVar2;
  int local_10;
  undefined4 local_c;
  
  if ((code *)*DAT_0e03efe0 == (code *)0x0) {
    return;
  }
  if (*(char *)(DAT_0e03efe0 + 1) == '\0') {
    return;
  }
  uVar1 = *param_1;
  local_10._1_3_ = (uint3)((uint)param_1 >> 8);
  if ((uVar1 & 0x4000) == 0) {
    local_c = *(undefined4 *)(param_1 + 3);
    if (uVar1 == 0x701) {
      local_10 = (uint)local_10._1_3_ << 8;
      goto LAB_0e03efd2;
    }
    if (uVar1 != 0x702) {
      return;
    }
    uVar2 = 1;
  }
  else {
    uVar2 = 2;
    local_c = param_2;
  }
  local_10 = CONCAT31(local_10._1_3_,uVar2);
LAB_0e03efd2:
  (*(code *)*DAT_0e03efe0)(&local_10,*(undefined4 *)(param_1 + 1));
  return;
}

