
void FUN_0e082f5e(int param_1,int param_2)

{
  short sVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  
  iVar2 = *(int *)(param_1 + 0x10);
  iVar3 = *(int *)(iVar2 + 0xa4);
  if ((int)((uint)*(byte *)(param_2 + 0x19) << 0x1f) < 0) {
    if (*(char *)(param_2 + 0x18) == '\0') {
      sVar1 = *(short *)(*(int *)(param_2 + 0xc) + 6);
      *(int *)(iVar2 + 0xa8) = param_2;
      if (iVar3 != 0) {
        *(undefined4 *)(iVar2 + 0xa4) = 0;
      }
      if (sVar1 == 0) {
        uVar4 = 3;
      }
      else {
        uVar4 = (**(byte **)(param_2 + 0xc) >> 7) + 1;
      }
      goto LAB_0e082f8c;
    }
  }
  else if (*(char *)(param_2 + 0x18) == '\0') {
    if (iVar3 == 1) {
      uVar4 = 5;
    }
    else if (iVar3 == 4) {
      uVar4 = 0;
      if (*(short *)(param_2 + 0x10) != 0) {
        uVar4 = 6;
      }
    }
    else {
      uVar4 = 6;
    }
    goto LAB_0e082f8c;
  }
  if (iVar3 == 5) {
    uVar4 = 0;
  }
  else if (iVar3 == 2) {
    uVar4 = (*(uint *)(iVar2 + 0x80) ^ 4) & 4;
  }
  else if (iVar3 == 3) {
    uVar4 = 0;
  }
  else {
    uVar4 = 6;
  }
LAB_0e082f8c:
  *(uint *)(iVar2 + 0xa4) = uVar4;
  return;
}

