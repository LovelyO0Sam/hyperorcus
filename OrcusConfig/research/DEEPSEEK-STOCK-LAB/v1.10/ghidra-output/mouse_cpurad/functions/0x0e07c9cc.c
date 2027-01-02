
void FUN_0e07c9cc(ushort *param_1,int param_2)

{
  ushort uVar1;
  uint3 uVar2;
  code *pcVar3;
  uint uVar4;
  undefined4 local_c;
  
  pcVar3 = (code *)*DAT_0e07ca0c;
  if (pcVar3 == (code *)0x0) {
    return;
  }
  if (*(char *)(DAT_0e07ca0c + 1) == '\0') {
    return;
  }
  uVar1 = *param_1;
  if ((uVar1 & 0x4000) == 0) {
    local_c._3_1_ = (undefined1)((uint)param_2 >> 0x18);
    uVar2 = CONCAT12(local_c._3_1_,param_1[3]);
    local_c = (uint)uVar2 << 8;
    if (uVar1 != 1) {
      uVar4 = uVar1 - 3;
      if (1 < uVar4) {
        return;
      }
      local_c = (uint)uVar2 << 8;
      goto LAB_0e07c9fc;
    }
    uVar4 = 2;
  }
  else {
    uVar4 = 1;
    local_c = param_2;
  }
  local_c = CONCAT31(local_c._1_3_,(char)uVar4);
LAB_0e07c9fc:
  (*pcVar3)(&local_c,*(undefined4 *)(param_1 + 1),pcVar3,uVar4,param_1);
  return;
}

