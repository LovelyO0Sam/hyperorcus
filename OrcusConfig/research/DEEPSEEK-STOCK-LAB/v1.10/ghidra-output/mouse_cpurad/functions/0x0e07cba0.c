
void FUN_0e07cba0(ushort *param_1,undefined4 param_2)

{
  undefined2 uVar1;
  code *pcVar2;
  int local_c;
  
  pcVar2 = (code *)*DAT_0e07cbd4;
  if ((pcVar2 != (code *)0x0) && (*(char *)(DAT_0e07cbd4 + 1) != '\0')) {
    local_c._1_3_ = (uint3)((uint)param_2 >> 8);
    if ((*param_1 & 0x4000) == 0) {
      if (*param_1 != 0x401) {
        return;
      }
      local_c = (uint)local_c._1_3_ << 8;
      uVar1 = 0x401;
    }
    else {
      uVar1 = 1;
      local_c = CONCAT31(local_c._1_3_,1);
    }
    (*pcVar2)(&local_c,*(undefined4 *)(param_1 + 1),uVar1,pcVar2,param_1);
  }
  return;
}

