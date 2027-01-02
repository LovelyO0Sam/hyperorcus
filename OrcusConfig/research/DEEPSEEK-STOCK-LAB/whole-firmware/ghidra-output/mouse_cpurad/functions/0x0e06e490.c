
void FUN_0e06e490(byte *param_1)

{
  undefined2 uVar1;
  undefined2 uVar2;
  byte *pbVar3;
  undefined2 *puVar4;
  undefined4 *puVar5;
  byte bVar6;
  int iVar7;
  int iVar8;
  
  puVar4 = DAT_0e06e50c;
  pbVar3 = DAT_0e06e508;
  if (param_1 != (byte *)0x0) {
    bVar6 = *param_1;
    if (*DAT_0e06e508 <= bVar6) {
      bVar6 = *DAT_0e06e508 - 1;
    }
    DAT_0e06e508[1] = bVar6;
    uVar1 = *(undefined2 *)(pbVar3 + (uint)bVar6 * 4 + 2);
    *puVar4 = uVar1;
    uVar2 = *(undefined2 *)(pbVar3 + (uint)bVar6 * 4 + 4);
    puVar4[1] = uVar2;
    iVar8 = DAT_0e06e510;
    iVar7 = (uint)*(byte *)(DAT_0e06e510 + 4) * 0xe9 + DAT_0e06e510;
    *(byte *)(iVar7 + 0x40) = bVar6;
    *(undefined2 *)(iVar7 + 0x37) = uVar1;
    *(undefined2 *)(iVar7 + 0x39) = uVar2;
    *(undefined1 *)(iVar7 + 0x5e) = 0;
    FUN_0e068c18();
    iVar8 = (uint)*(byte *)(iVar8 + 4) * 0xe9 + iVar8;
    if (*(char *)(iVar8 + 0x5e) != '\0') {
      *(undefined1 *)(iVar8 + 0x5e) = 0;
    }
    FUN_0e0737f4(8,0xff);
    FUN_0e07022c(1);
    puVar5 = DAT_0e06e514;
    *(undefined1 *)((int)DAT_0e06e514 + 9) = 1;
    *puVar5 = 0;
    *(undefined2 *)(puVar5 + 1) = 0;
    *(undefined1 *)((int)puVar5 + 7) = 1;
  }
  return;
}

