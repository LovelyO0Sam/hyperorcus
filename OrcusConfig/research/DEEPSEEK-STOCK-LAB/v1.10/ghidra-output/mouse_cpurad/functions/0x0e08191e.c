
int FUN_0e08191e(int param_1,int *param_2,undefined4 param_3,undefined4 param_4)

{
  byte bVar1;
  int *piVar2;
  char cVar3;
  undefined4 *puVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  
  FUN_0e07d594(param_1 + 4,param_2,0xffffffff,0xffffffff,param_4);
  iVar7 = *(int *)(param_1 + 0x78);
  if (((iVar7 == 0) || (iVar6 = *(int *)(param_1 + 0x74), iVar6 == 0)) ||
     ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1f) < 0)) {
    iVar5 = -1;
  }
  else {
    if (*(int *)(param_1 + 0x50) == 0) {
      *(int *)(param_1 + 0x50) = param_1 + 0x50;
      *(int *)(param_1 + 0x54) = param_1 + 0x50;
    }
    if (*param_2 == 0) {
      if (*(char *)((int)param_2 + 0x15) == '\x0f') {
        if (((char)param_2[2] == '\x01') && (iVar5 = FUN_0e081894(param_1,param_2[3]), iVar5 != 0))
        goto LAB_0e0819a0;
        puVar4 = *(undefined4 **)(param_1 + 0x54);
        *param_2 = param_1 + 0x50;
        param_2[1] = (int)puVar4;
        *puVar4 = param_2;
        *(int **)(param_1 + 0x54) = param_2;
      }
      if (*(char *)((int)param_2 + 0x15) == '\x03') {
        piVar2 = *(int **)(param_1 + 0x50);
        if ((int *)(param_1 + 0x50) != piVar2) {
          for (; piVar2 != (int *)0x0; piVar2 = (int *)*piVar2) {
            if (*(char *)((int)piVar2 + 0x15) == '\x03') {
              bVar1 = *(byte *)(piVar2 + 2);
              if ((piVar2 == *(int **)(param_1 + 0x54)) || (iVar5 = *piVar2, iVar5 == 0)) {
                cVar3 = bVar1 + 1;
                goto LAB_0e081a00;
              }
              if ((*(char *)(iVar5 + 0x15) != '\x03') || ((uint)bVar1 != *(byte *)(iVar5 + 8) - 1))
              {
                *(byte *)(param_2 + 2) = bVar1 + 1;
                puVar4 = *(undefined4 **)(iVar5 + 4);
                *param_2 = iVar5;
                param_2[1] = (int)puVar4;
                *puVar4 = param_2;
                *(int **)(iVar5 + 4) = param_2;
                goto LAB_0e0819c0;
              }
            }
            else if (piVar2 == *(int **)(param_1 + 0x54)) break;
          }
        }
        cVar3 = '\0';
LAB_0e081a00:
        *(char *)(param_2 + 2) = cVar3;
        puVar4 = *(undefined4 **)(param_1 + 0x54);
        *param_2 = param_1 + 0x50;
        param_2[1] = (int)puVar4;
        *puVar4 = param_2;
        *(int **)(param_1 + 0x54) = param_2;
LAB_0e0819c0:
        cVar3 = *(char *)((int)param_2 + 9);
        if (cVar3 == '\x02') {
          iVar5 = param_2[2];
          *(char *)(iVar7 + 0xf) = (char)iVar5;
          *(char *)(iVar6 + 0xf) = (char)iVar5;
        }
        else if (cVar3 == '\x03') {
          iVar5 = param_2[2];
          *(char *)(iVar7 + 0x10) = (char)iVar5;
          *(char *)(iVar6 + 0x10) = (char)iVar5;
        }
        else if (cVar3 == '\x01') {
          iVar5 = param_2[2];
          *(char *)(iVar7 + 0xe) = (char)iVar5;
          *(char *)(iVar6 + 0xe) = (char)iVar5;
        }
      }
      iVar5 = 0;
    }
    else {
      iVar5 = -0x78;
    }
  }
LAB_0e0819a0:
  FUN_0e07d684(param_1 + 4);
  return iVar5;
}

