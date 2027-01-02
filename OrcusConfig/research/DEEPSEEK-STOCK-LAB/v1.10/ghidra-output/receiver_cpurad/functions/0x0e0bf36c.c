
int FUN_0e0bf36c(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int *piVar2;
  uint uVar3;
  
  piVar2 = *(int **)(param_2 + 0xc);
  do {
    if (piVar2 == (int *)0x0) {
      return 0;
    }
    uVar3 = 1;
    do {
      if (piVar2[3] == 0) break;
      iVar1 = (uVar3 & 0x7f) + 0x10;
      if (((int)(((uint)piVar2[3] >> iVar1) << 0x1f) < 0) &&
         (iVar1 = FUN_0e0bf4dc(*(undefined4 *)(param_1 + 0x18),(uVar3 | 0xffffff80) & 0xff,
                               piVar2 + 3,iVar1,param_4), iVar1 != 0)) {
        return iVar1;
      }
      iVar1 = ((uint)piVar2[3] >> (uVar3 & 0xff)) << 0x1f;
      if ((iVar1 < 0) &&
         (iVar1 = FUN_0e0bf4dc(*(undefined4 *)(param_1 + 0x18),uVar3 & 0xff,piVar2 + 3,iVar1,param_4
                              ), iVar1 != 0)) {
        return iVar1;
      }
      uVar3 = uVar3 + 1;
    } while (uVar3 != 0x10);
    piVar2 = (int *)*piVar2;
  } while( true );
}

