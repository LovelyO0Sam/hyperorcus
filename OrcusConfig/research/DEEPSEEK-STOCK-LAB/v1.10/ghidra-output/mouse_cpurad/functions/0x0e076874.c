
undefined4 FUN_0e076874(int param_1,int param_2,char param_3,int param_4)

{
  ushort uVar1;
  uint uVar2;
  int iVar3;
  undefined4 uVar4;
  uint uVar5;
  uint uVar6;
  code *pcVar7;
  undefined4 *puVar8;
  int iVar9;
  byte *pbVar10;
  int *piVar11;
  byte local_2c;
  undefined1 uStack_2b;
  undefined2 uStack_2a;
  undefined4 uStack_28;
  byte local_24;
  
  uVar2 = FUN_0e08169e();
  if (param_4 != 0) {
    iVar3 = FUN_0e0816a8(param_1);
    if (iVar3 != 1) goto LAB_0e076894;
    uVar2 = (uint)(uVar2 == 0);
  }
  iVar3 = FUN_0e081dee(param_1,uVar2,param_3 + '\x01');
  if (iVar3 != 0) {
    pbVar10 = *(byte **)(iVar3 + 4);
    if (param_4 != 0) {
      uVar4 = *(undefined4 *)pbVar10;
      uStack_28 = *(undefined4 *)(pbVar10 + 4);
      local_24 = pbVar10[8];
      pbVar10 = &local_2c;
      uStack_2a = (undefined2)((uint)uVar4 >> 0x10);
      _local_2c = CONCAT11(7,(byte)uVar4);
    }
    iVar9 = param_2 + 0xc;
    uVar5 = FUN_0e0814fa(iVar9);
    uVar6 = (uint)*pbVar10;
    if (uVar5 < uVar6) {
      uVar6 = FUN_0e0814fa(iVar9);
    }
    FUN_0e081490(iVar9,pbVar10,uVar6);
    for (piVar11 = *(int **)(iVar3 + 0xc); piVar11 != (int *)0x0; piVar11 = (int *)*piVar11) {
      pcVar7 = *(code **)(*(int *)(piVar11[1] + 8) + 0x30);
      if ((pcVar7 != (code *)0x0) && (iVar3 = (*pcVar7)(piVar11[1],uVar2), iVar3 != 0)) {
        puVar8 = (undefined4 *)(iVar3 + -4);
        while( true ) {
          puVar8 = puVar8 + 1;
          if (((char *)*puVar8 == (char *)0x0) || (*(char *)*puVar8 == '\0')) break;
          uVar5 = FUN_0e0814fa(iVar9);
          uVar6 = (uint)*(byte *)*puVar8;
          if (uVar5 < uVar6) {
            uVar1 = FUN_0e0814fa(iVar9);
            uVar6 = (uint)uVar1;
          }
          FUN_0e081490(iVar9,*puVar8,uVar6);
        }
      }
    }
    if ((uint)*(ushort *)(param_1 + 0x2e) < (uint)*(ushort *)(param_2 + 0x10)) {
      FUN_0e0814dc(iVar9,(uint)*(ushort *)(param_2 + 0x10) - (uint)*(ushort *)(param_1 + 0x2e));
      return 0;
    }
    return 0;
  }
LAB_0e076894:
  iVar3 = FUN_0e0887ac();
  *(undefined4 *)(DAT_0e07696c + iVar3) = 0xffffff7a;
  return 0;
}

