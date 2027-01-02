
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e0901c6(void)

{
  undefined1 in_q0 [16];
  undefined1 auVar1 [16];
  undefined1 in_q7 [16];
  
  auVar1 = VectorAdd(in_q7,in_q0,1,1);
  SatQ(auVar1,1,1);
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

