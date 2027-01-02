
uint FUN_0e0bb954(undefined4 *param_1,int *param_2)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  bool bVar6;
  
  uVar2 = param_1[3];
  uVar5 = (uVar2 & 3) >> 1;
  if ((int)(uVar2 << 0x1e) < 0) {
LAB_0e0bb9c2:
    uVar5 = 0xfffffff0;
  }
  else {
    if ((int)(uVar2 << 0x1d) < 0) goto LAB_0e0bb9a2;
    if (*param_2 == 0) {
      *param_2 = param_1[2];
    }
    bVar6 = (int)(param_1[3] << 0x1f) < 0;
    if (bVar6) {
      uVar5 = 2;
      *param_2 = param_1[2];
    }
    iVar4 = *param_2;
    if (!bVar6) {
      uVar5 = 1;
    }
    if (iVar4 == 0) {
      uVar5 = 0xffffffea;
      goto LAB_0e0bb9a2;
    }
    if (*(int *)(DAT_0e0bba08 + 8) == *(int *)(iVar4 + 0x90)) {
      iVar1 = FUN_0e0c2360();
      iVar3 = *(int *)(iVar4 + 0xac);
      if (iVar1 != 0) goto LAB_0e0bb996;
      if (iVar3 << 0x1f < 0) {
        if ((-1 < iVar3 << 0x1c) || (iVar3 << 0x1d < 0)) goto LAB_0e0bb9d4;
        goto LAB_0e0bb9c2;
      }
    }
    else {
      iVar3 = *(int *)(iVar4 + 0xac);
LAB_0e0bb996:
      if (iVar3 << 0x1f < 0) {
        if ((-1 < iVar3 << 0x1d) && (-1 < iVar3 << 0x1c)) {
LAB_0e0bb9d4:
          *param_1 = 0;
          if (*(undefined4 **)(iVar4 + 0x98) == (undefined4 *)0x0) {
            *(undefined4 **)(iVar4 + 0x94) = param_1;
            *(undefined4 **)(iVar4 + 0x98) = param_1;
          }
          else {
            **(undefined4 **)(iVar4 + 0x98) = param_1;
            *(undefined4 **)(iVar4 + 0x98) = param_1;
          }
          FUN_0e0c21d2(iVar4);
          param_1[3] = param_1[3] | 4;
          param_1[2] = *param_2;
          return uVar5;
        }
        goto LAB_0e0bb9c2;
      }
    }
    uVar5 = 0xffffffed;
  }
LAB_0e0bb9a2:
  *param_2 = 0;
  return uVar5;
}

